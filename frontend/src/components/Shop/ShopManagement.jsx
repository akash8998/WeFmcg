import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Label } from '../ui/label';
import { Textarea } from '../ui/textarea';
import { Badge } from '../ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { useAuth } from '../../context/AuthContext';
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from '../ui/table';
import { Alert, AlertDescription } from '../ui/alert';
import { 
  Plus, 
  Edit, 
  Eye, 
  Check, 
  X, 
  Upload,
  Building2,
  Phone,
  MapPin,
  FileText,
  ThumbsUp,
  ThumbsDown
} from 'lucide-react';

const ShopManagement = () => {
  const { user } = useAuth();
  const [shops, setShops] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showAddForm, setShowAddForm] = useState(false);
  const [selectedShop, setSelectedShop] = useState(null);
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  const [newShop, setNewShop] = useState({
    name: '',
    gstNumber: '',
    phone: '',
    address: '',
    city: '',
    state: '',
    pincode: '',
    dealsWith: '',
    category: '',
    ownerName: '',
    email: '',
    establishedYear: ''
  });

  // Mock data for demonstration
  const mockShops = [
    {
      id: '1',
      name: 'Sharma General Store',
      gstNumber: '27ABCDE1234F1Z5',
      phone: '+91 9876543210',
      address: '123, Main Street, Andheri West',
      city: 'Mumbai',
      state: 'Maharashtra',
      pincode: '400058',
      dealsWith: ['Groceries', 'Daily Essentials', 'Snacks', 'Beverages'],
      category: 'grocery',
      ownerName: 'Rajesh Sharma',
      email: 'rajesh.sharma@example.com',
      establishedYear: 2015,
      status: user?.role === 'admin' ? 'pending_approval' : 'active',
      uploadedBy: 'admin_user',
      uploadedByName: 'System Administrator',
      ownerFeedback: null,
      ownerApproval: null,
      feedbackStatus: 'pending',
      createdAt: '2025-01-15T10:30:00Z'
    },
    {
      id: '2',
      name: 'Patel Electronics Hub',
      gstNumber: '24FGHIJ5678K2L9',
      phone: '+91 9876543211',
      address: '456, Commercial Complex, Satellite',
      city: 'Ahmedabad',
      state: 'Gujarat',
      pincode: '380015',
      dealsWith: ['Mobile Phones', 'Laptops', 'Home Appliances', 'Accessories'],
      category: 'electronics',
      ownerName: 'Amit Patel',
      email: 'amit.patel@example.com',
      establishedYear: 2018,
      status: 'active',
      uploadedBy: 'admin_user',
      uploadedByName: 'System Administrator',
      ownerFeedback: 'Excellent platform for business networking. Very satisfied with the service.',
      ownerApproval: true,
      feedbackStatus: 'approved',
      feedbackGivenAt: '2025-01-10T14:20:00Z',
      createdAt: '2025-01-10T09:15:00Z'
    }
  ];

  useEffect(() => {
    loadShops();
  }, []);

  const loadShops = () => {
    setLoading(true);
    // Simulate API call
    setTimeout(() => {
      setShops(mockShops);
      setLoading(false);
    }, 1000);
  };

  const handleAddShop = (e) => {
    e.preventDefault();
    setLoading(true);
    
    // Simulate API call
    setTimeout(() => {
      const shop = {
        ...newShop,
        id: Date.now().toString(),
        dealsWith: newShop.dealsWith.split(',').map(item => item.trim()),
        status: 'pending_approval',
        uploadedBy: user.id,
        uploadedByName: user.full_name,
        createdAt: new Date().toISOString()
      };
      
      setShops([shop, ...shops]);
      setNewShop({
        name: '',
        gstNumber: '',
        phone: '',
        address: '',
        city: '',
        state: '',
        pincode: '',
        dealsWith: '',
        category: '',
        ownerName: '',
        email: '',
        establishedYear: ''
      });
      setShowAddForm(false);
      setSuccess('Shop added successfully!');
      setLoading(false);
      setTimeout(() => setSuccess(''), 3000);
    }, 1000);
  };

  const handleProvideFeedback = (shopId, approval) => {
    if (!feedback.trim()) {
      setError('Please provide feedback before submitting.');
      setTimeout(() => setError(''), 3000);
      return;
    }

    setLoading(true);
    
    // Simulate API call
    setTimeout(() => {
      setShops(shops.map(shop => 
        shop.id === shopId 
          ? {
              ...shop,
              ownerFeedback: feedback,
              ownerApproval: approval,
              feedbackStatus: 'approved',
              feedbackGivenAt: new Date().toISOString(),
              feedbackBy: user.id,
              feedbackByName: user.full_name
            }
          : shop
      ));
      
      setFeedback('');
      setSelectedShop(null);
      setSuccess(`Feedback submitted successfully! Shop ${approval ? 'approved' : 'rejected'}.`);
      setLoading(false);
      setTimeout(() => setSuccess(''), 3000);
    }, 1000);
  };

  const getStatusBadge = (status) => {
    const colors = {
      active: 'bg-green-100 text-green-800',
      pending_approval: 'bg-yellow-100 text-yellow-800',
      inactive: 'bg-gray-100 text-gray-800',
      suspended: 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getCategoryIcon = (category) => {
    return <Building2 className="h-4 w-4" />;
  };

  return (
    <div className="container mx-auto p-6" data-testid="shop-management">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Shop Management</h1>
          <p className="text-gray-600 mt-1">
            {user?.role === 'admin' ? 'Manage all shops in the system' : 'View and provide feedback on shops'}
          </p>
        </div>
        
        {user?.role === 'admin' && (
          <Button onClick={() => setShowAddForm(true)} className="bg-blue-600 hover:bg-blue-700">
            <Plus className="h-4 w-4 mr-2" />
            Add Shop
          </Button>
        )}
      </div>

      {/* Alerts */}
      {error && (
        <Alert variant="destructive" className="mb-6">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
      
      {success && (
        <Alert className="mb-6">
          <AlertDescription className="text-green-600">{success}</AlertDescription>
        </Alert>
      )}

      {/* Add Shop Form - Admin Only */}
      {showAddForm && user?.role === 'admin' && (
        <Card className="mb-6">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Upload className="h-5 w-5" />
              Add New Shop
            </CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleAddShop} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="name">Shop Name *</Label>
                  <Input
                    id="name"
                    required
                    value={newShop.name}
                    onChange={(e) => setNewShop({...newShop, name: e.target.value})}
                    placeholder="Enter shop name"
                  />
                </div>
                
                <div>
                  <Label htmlFor="gstNumber">GST Number *</Label>
                  <Input
                    id="gstNumber"
                    required
                    value={newShop.gstNumber}
                    onChange={(e) => setNewShop({...newShop, gstNumber: e.target.value})}
                    placeholder="e.g., 27ABCDE1234F1Z5"
                  />
                </div>
                
                <div>
                  <Label htmlFor="phone">Phone Number *</Label>
                  <Input
                    id="phone"
                    required
                    value={newShop.phone}
                    onChange={(e) => setNewShop({...newShop, phone: e.target.value})}
                    placeholder="Enter phone number"
                  />
                </div>
                
                <div>
                  <Label htmlFor="ownerName">Owner Name</Label>
                  <Input
                    id="ownerName"
                    value={newShop.ownerName}
                    onChange={(e) => setNewShop({...newShop, ownerName: e.target.value})}
                    placeholder="Enter owner name"
                  />
                </div>
              </div>
              
              <div>
                <Label htmlFor="address">Address *</Label>
                <Input
                  id="address"
                  required
                  value={newShop.address}
                  onChange={(e) => setNewShop({...newShop, address: e.target.value})}
                  placeholder="Enter complete address"
                />
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <Label htmlFor="city">City *</Label>
                  <Input
                    id="city"
                    required
                    value={newShop.city}
                    onChange={(e) => setNewShop({...newShop, city: e.target.value})}
                    placeholder="City"
                  />
                </div>
                
                <div>
                  <Label htmlFor="state">State *</Label>
                  <Input
                    id="state"
                    required
                    value={newShop.state}
                    onChange={(e) => setNewShop({...newShop, state: e.target.value})}
                    placeholder="State"
                  />
                </div>
                
                <div>
                  <Label htmlFor="pincode">PIN Code *</Label>
                  <Input
                    id="pincode"
                    required
                    value={newShop.pincode}
                    onChange={(e) => setNewShop({...newShop, pincode: e.target.value})}
                    placeholder="PIN Code"
                  />
                </div>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="category">Category *</Label>
                  <Select value={newShop.category} onValueChange={(value) => setNewShop({...newShop, category: value})}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select category" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="grocery">Grocery</SelectItem>
                      <SelectItem value="electronics">Electronics</SelectItem>
                      <SelectItem value="clothing">Clothing</SelectItem>
                      <SelectItem value="pharmacy">Pharmacy</SelectItem>
                      <SelectItem value="hardware">Hardware</SelectItem>
                      <SelectItem value="fmcg">FMCG</SelectItem>
                      <SelectItem value="wholesale">Wholesale</SelectItem>
                      <SelectItem value="retail">Retail</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                
                <div>
                  <Label htmlFor="establishedYear">Established Year</Label>
                  <Input
                    id="establishedYear"
                    type="number"
                    value={newShop.establishedYear}
                    onChange={(e) => setNewShop({...newShop, establishedYear: e.target.value})}
                    placeholder="e.g., 2020"
                  />
                </div>
              </div>
              
              <div>
                <Label htmlFor="dealsWith">Deals With *</Label>
                <Input
                  id="dealsWith"
                  required
                  value={newShop.dealsWith}
                  onChange={(e) => setNewShop({...newShop, dealsWith: e.target.value})}
                  placeholder="e.g., Groceries, Daily Essentials, Snacks (comma-separated)"
                />
              </div>
              
              <div className="flex gap-2 pt-4">
                <Button type="submit" disabled={loading}>
                  {loading ? 'Adding...' : 'Add Shop'}
                </Button>
                <Button type="button" variant="outline" onClick={() => setShowAddForm(false)}>
                  Cancel
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Shops List */}
      <Card>
        <CardHeader>
          <CardTitle>
            {user?.role === 'admin' ? `All Shops (${shops.length})` : `Shops for Review (${shops.length})`}
          </CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex justify-center items-center h-32">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Shop Details</TableHead>
                    <TableHead>Contact & Location</TableHead>
                    <TableHead>Business Info</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Feedback</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {shops.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-8 text-gray-500">
                        No shops found
                      </TableCell>
                    </TableRow>
                  ) : (
                    shops.map((shop) => (
                      <TableRow key={shop.id}>
                        <TableCell>
                          <div>
                            <div className="flex items-center space-x-2 mb-1">
                              {getCategoryIcon(shop.category)}
                              <span className="font-medium text-gray-900">{shop.name}</span>
                            </div>
                            <div className="text-sm text-gray-500">GST: {shop.gstNumber}</div>
                            {shop.ownerName && (
                              <div className="text-sm text-gray-500">Owner: {shop.ownerName}</div>
                            )}
                          </div>
                        </TableCell>
                        
                        <TableCell>
                          <div className="space-y-1">
                            <div className="flex items-center space-x-1 text-sm">
                              <Phone className="h-3 w-3 text-gray-400" />
                              <span>{shop.phone}</span>
                            </div>
                            <div className="flex items-start space-x-1 text-sm text-gray-600">
                              <MapPin className="h-3 w-3 text-gray-400 mt-0.5" />
                              <span>{shop.address}, {shop.city}, {shop.state} - {shop.pincode}</span>
                            </div>
                          </div>
                        </TableCell>
                        
                        <TableCell>
                          <div>
                            <Badge className="mb-2 capitalize">{shop.category}</Badge>
                            <div className="text-sm text-gray-600">
                              <div className="font-medium">Deals with:</div>
                              <div className="flex flex-wrap gap-1 mt-1">
                                {shop.dealsWith.slice(0, 2).map((item, index) => (
                                  <Badge key={index} variant="outline" className="text-xs">
                                    {item}
                                  </Badge>
                                ))}
                                {shop.dealsWith.length > 2 && (
                                  <Badge variant="outline" className="text-xs">
                                    +{shop.dealsWith.length - 2} more
                                  </Badge>
                                )}
                              </div>
                            </div>
                          </div>
                        </TableCell>
                        
                        <TableCell>
                          <Badge className={getStatusBadge(shop.status)}>
                            {shop.status.replace('_', ' ').toUpperCase()}
                          </Badge>
                        </TableCell>
                        
                        <TableCell>
                          {shop.ownerFeedback ? (
                            <div>
                              <div className="flex items-center space-x-1 mb-1">
                                {shop.ownerApproval ? (
                                  <ThumbsUp className="h-3 w-3 text-green-600" />
                                ) : (
                                  <ThumbsDown className="h-3 w-3 text-red-600" />
                                )}
                                <span className="text-xs font-medium">
                                  {shop.ownerApproval ? 'Approved' : 'Rejected'}
                                </span>
                              </div>
                              <div className="text-sm text-gray-600 line-clamp-2">
                                {shop.ownerFeedback}
                              </div>
                            </div>
                          ) : (
                            <span className="text-sm text-gray-500">No feedback yet</span>
                          )}
                        </TableCell>
                        
                        <TableCell>
                          <div className="flex items-center space-x-2">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => setSelectedShop(shop)}
                            >
                              <Eye className="h-3 w-3 mr-1" />
                              View
                            </Button>
                            
                            {user?.role === 'owner' && !shop.ownerFeedback && (
                              <Button
                                size="sm"
                                onClick={() => setSelectedShop(shop)}
                              >
                                <FileText className="h-3 w-3 mr-1" />
                                Feedback
                              </Button>
                            )}
                          </div>
                        </TableCell>
                      </TableRow>
                    ))
                  )}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Shop Detail Modal */}
      {selectedShop && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-4xl max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-start mb-6">
              <div>
                <h2 className="text-2xl font-bold text-gray-900">{selectedShop.name}</h2>
                <p className="text-gray-600">{selectedShop.category.toUpperCase()} • GST: {selectedShop.gstNumber}</p>
              </div>
              <Button variant="outline" onClick={() => setSelectedShop(null)}>×</Button>
            </div>
            
            {/* Shop Details Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Contact Information</h3>
                <div className="space-y-2">
                  <div className="flex items-center space-x-2">
                    <Phone className="h-4 w-4 text-gray-400" />
                    <span>{selectedShop.phone}</span>
                  </div>
                  <div className="flex items-start space-x-2">
                    <MapPin className="h-4 w-4 text-gray-400 mt-0.5" />
                    <div>
                      <div>{selectedShop.address}</div>
                      <div>{selectedShop.city}, {selectedShop.state} - {selectedShop.pincode}</div>
                    </div>
                  </div>
                  {selectedShop.email && (
                    <div className="flex items-center space-x-2">
                      <Mail className="h-4 w-4 text-gray-400" />
                      <span>{selectedShop.email}</span>
                    </div>
                  )}
                </div>
              </div>
              
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Business Information</h3>
                <div className="space-y-2">
                  <div><span className="font-medium">Category:</span> {selectedShop.category}</div>
                  {selectedShop.ownerName && (
                    <div><span className="font-medium">Owner:</span> {selectedShop.ownerName}</div>
                  )}
                  {selectedShop.establishedYear && (
                    <div><span className="font-medium">Established:</span> {selectedShop.establishedYear}</div>
                  )}
                  <div className="mt-3">
                    <span className="font-medium">Deals with:</span>
                    <div className="flex flex-wrap gap-2 mt-1">
                      {selectedShop.dealsWith.map((item, index) => (
                        <Badge key={index} variant="secondary">{item}</Badge>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            {/* Feedback Section - Owner Only */}
            {user?.role === 'owner' && !selectedShop.ownerFeedback && (
              <div className="border-t pt-6">
                <h3 className="font-semibold text-gray-900 mb-3">Provide Feedback</h3>
                <Textarea
                  placeholder="Share your thoughts about this shop..."
                  value={feedback}
                  onChange={(e) => setFeedback(e.target.value)}
                  rows={4}
                  className="mb-4"
                />
                <div className="flex space-x-4">
                  <Button 
                    onClick={() => handleProvideFeedback(selectedShop.id, true)}
                    className="bg-green-600 hover:bg-green-700"
                    disabled={loading}
                  >
                    <ThumbsUp className="h-4 w-4 mr-2" />
                    Yes - Approve
                  </Button>
                  <Button 
                    onClick={() => handleProvideFeedback(selectedShop.id, false)}
                    variant="destructive"
                    disabled={loading}
                  >
                    <ThumbsDown className="h-4 w-4 mr-2" />
                    No - Reject
                  </Button>
                </div>
              </div>
            )}
            
            {/* Existing Feedback Display */}
            {selectedShop.ownerFeedback && (
              <div className="border-t pt-6">
                <h3 className="font-semibold text-gray-900 mb-3">Owner Feedback</h3>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <div className="flex items-center space-x-2 mb-2">
                    {selectedShop.ownerApproval ? (
                      <ThumbsUp className="h-4 w-4 text-green-600" />
                    ) : (
                      <ThumbsDown className="h-4 w-4 text-red-600" />
                    )}
                    <span className="font-medium">
                      {selectedShop.ownerApproval ? 'Approved' : 'Rejected'}
                    </span>
                    <span className="text-sm text-gray-500">
                      • {new Date(selectedShop.feedbackGivenAt).toLocaleDateString()}
                    </span>
                  </div>
                  <p className="text-gray-700">{selectedShop.ownerFeedback}</p>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ShopManagement;