import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Badge } from '../ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Checkbox } from '../ui/checkbox';
import { Slider } from '../ui/slider';
import { Avatar, AvatarFallback, AvatarImage } from '../ui/avatar';
import { 
  Search, 
  Filter, 
  MapPin, 
  Briefcase, 
  Clock, 
  Star,
  Eye,
  Phone,
  Mail,
  CheckCircle
} from 'lucide-react';

const TalentSearchDashboard = () => {
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  
  // Search and Filter State
  const [searchFilters, setSearchFilters] = useState({
    jobTitle: '',
    keyword: '',
    name: '',
    location: '',
    jobRole: '',
    experienceLevel: '',
    availability: '',
    keySkills: []
  });
  
  // Quick Stats
  const [stats, setStats] = useState({
    activeJobPosts: 12,
    shortlistedCandidates: 45,
    totalCandidates: 1250
  });

  // Mock data for demonstration
  const mockCandidates = [
    {
      id: '1',
      name: 'Rajesh Kumar',
      currentLocation: 'Mumbai, Maharashtra',
      targetRole: 'logistics',
      experienceLevel: '3-5 years',
      keySkills: ['Tally', 'Inventory Management', 'Supply Chain'],
      availability: 'immediate',
      professionalSummary: 'Experienced logistics professional with 4 years in FMCG distribution. Specialized in inventory management and supply chain optimization.',
      targetSalary: '₹3.5-4.5 LPA',
      phone: '+91 9876543210',
      email: 'rajesh.kumar@example.com',
      profileImage: null
    },
    {
      id: '2', 
      name: 'Priya Sharma',
      currentLocation: 'Delhi, NCR',
      targetRole: 'sales',
      experienceLevel: '0-2 years',
      keySkills: ['Sales', 'Customer Relations', 'Lead Generation'],
      availability: '1 month notice',
      professionalSummary: 'Dynamic sales professional with proven track record in B2B sales. Strong communication skills and customer-focused approach.',
      targetSalary: '₹2.5-3.5 LPA',
      phone: '+91 9876543211',
      email: 'priya.sharma@example.com',
      profileImage: null
    },
    {
      id: '3',
      name: 'Amit Patel',
      currentLocation: 'Ahmedabad, Gujarat',
      targetRole: 'billing',
      experienceLevel: '6-8 years',
      keySkills: ['Tally', 'GST', 'Accounting', 'Financial Analysis'],
      availability: 'immediate',
      professionalSummary: 'Senior billing specialist with expertise in GST compliance and financial reporting. Proficient in multiple accounting software.',
      targetSalary: '₹4.5-6 LPA',
      phone: '+91 9876543212',
      email: 'amit.patel@example.com',
      profileImage: null
    }
  ];

  useEffect(() => {
    setCandidates(mockCandidates);
  }, []);

  const handleSearch = () => {
    setLoading(true);
    // Simulate API call
    setTimeout(() => {
      setCandidates(mockCandidates);
      setLoading(false);
    }, 1000);
  };

  const handleShortlist = (candidateId) => {
    console.log('Shortlisting candidate:', candidateId);
    // TODO: API call to shortlist candidate
  };

  const handleContact = (candidateId) => {
    console.log('Contacting candidate:', candidateId);
    // TODO: Open contact modal or form
  };

  const getRoleColor = (role) => {
    const colors = {
      logistics: 'bg-blue-100 text-blue-800',
      sales: 'bg-green-100 text-green-800',
      billing: 'bg-purple-100 text-purple-800',
      delivery: 'bg-orange-100 text-orange-800'
    };
    return colors[role] || 'bg-gray-100 text-gray-800';
  };

  const getExperienceColor = (level) => {
    if (level.includes('0-2')) return 'bg-green-100 text-green-800';
    if (level.includes('3-5')) return 'bg-blue-100 text-blue-800';
    if (level.includes('6-8')) return 'bg-purple-100 text-purple-800';
    return 'bg-red-100 text-red-800';
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Left Sidebar - Filters */}
      <div className="w-80 bg-white border-r border-gray-200 p-6 overflow-y-auto">
        <div className="mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Search Filters</h2>
          
          {/* Job Title Search */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">Job Title</label>
            <Input
              placeholder="e.g. Sales Manager, Logistics Executive"
              value={searchFilters.jobTitle}
              onChange={(e) => setSearchFilters({...searchFilters, jobTitle: e.target.value})}
            />
          </div>
          
          {/* Keyword Search */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">Keyword</label>
            <Input
              placeholder="e.g. Tally, Inventory Management"
              value={searchFilters.keyword}
              onChange={(e) => setSearchFilters({...searchFilters, keyword: e.target.value})}
            />
          </div>
          
          {/* Name Search */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">Candidate Name</label>
            <Input
              placeholder="Search by name"
              value={searchFilters.name}
              onChange={(e) => setSearchFilters({...searchFilters, name: e.target.value})}
            />
          </div>
        </div>
        
        {/* Location Filter */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">Location</label>
          <Select value={searchFilters.location} onValueChange={(value) => setSearchFilters({...searchFilters, location: value})}>
            <SelectTrigger>
              <SelectValue placeholder="Select city/state" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Locations</SelectItem>
              <SelectItem value="mumbai">Mumbai, Maharashtra</SelectItem>
              <SelectItem value="delhi">Delhi, NCR</SelectItem>
              <SelectItem value="bangalore">Bangalore, Karnataka</SelectItem>
              <SelectItem value="pune">Pune, Maharashtra</SelectItem>
              <SelectItem value="ahmedabad">Ahmedabad, Gujarat</SelectItem>
            </SelectContent>
          </Select>
        </div>
        
        {/* Job Role Filter */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">Job Role</label>
          <div className="space-y-2">
            {[
              { value: 'logistics', label: 'Logistics' },
              { value: 'sales', label: 'Sales' },
              { value: 'billing', label: 'Billing' },
              { value: 'delivery', label: 'Delivery' }
            ].map((role) => (
              <div key={role.value} className="flex items-center space-x-2">
                <Checkbox 
                  id={role.value}
                  checked={searchFilters.jobRole === role.value}
                  onCheckedChange={(checked) => 
                    setSearchFilters({...searchFilters, jobRole: checked ? role.value : ''})
                  }
                />
                <label htmlFor={role.value} className="text-sm text-gray-700">{role.label}</label>
              </div>
            ))}
          </div>
        </div>
        
        {/* Experience Level */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">Experience Level</label>
          <Select value={searchFilters.experienceLevel} onValueChange={(value) => setSearchFilters({...searchFilters, experienceLevel: value})}>
            <SelectTrigger>
              <SelectValue placeholder="Select experience" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Experience</SelectItem>
              <SelectItem value="0-2 years">0-2 years</SelectItem>
              <SelectItem value="3-5 years">3-5 years</SelectItem>
              <SelectItem value="6-8 years">6-8 years</SelectItem>
              <SelectItem value="9+ years">9+ years</SelectItem>
            </SelectContent>
          </Select>
        </div>
        
        {/* Availability */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">Availability</label>
          <Select value={searchFilters.availability} onValueChange={(value) => setSearchFilters({...searchFilters, availability: value})}>
            <SelectTrigger>
              <SelectValue placeholder="Select availability" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Availability</SelectItem>
              <SelectItem value="immediate">Immediate</SelectItem>
              <SelectItem value="1 month notice">1 Month Notice</SelectItem>
              <SelectItem value="2 months notice">2 Months Notice</SelectItem>
              <SelectItem value="3 months notice">3 Months Notice</SelectItem>
            </SelectContent>
          </Select>
        </div>
        
        {/* Key Skills */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">Key Skills</label>
          <div className="space-y-2">
            {[
              'Tally', 'Inventory Management', 'GST', 'Sales', 
              'Customer Relations', 'Supply Chain', 'Logistics'
            ].map((skill) => (
              <div key={skill} className="flex items-center space-x-2">
                <Checkbox 
                  id={skill}
                  checked={searchFilters.keySkills.includes(skill)}
                  onCheckedChange={(checked) => {
                    if (checked) {
                      setSearchFilters({...searchFilters, keySkills: [...searchFilters.keySkills, skill]});
                    } else {
                      setSearchFilters({...searchFilters, keySkills: searchFilters.keySkills.filter(s => s !== skill)});
                    }
                  }}
                />
                <label htmlFor={skill} className="text-sm text-gray-700">{skill}</label>
              </div>
            ))}
          </div>
        </div>
        
        <Button onClick={handleSearch} className="w-full">
          <Search className="h-4 w-4 mr-2" />
          Apply Filters
        </Button>
      </div>
      
      {/* Main Content Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Talent Pool Search</h1>
              <p className="text-gray-600 mt-1">Find the perfect candidates for your team</p>
            </div>
            
            {/* Quick Stats */}
            <div className="flex items-center space-x-6">
              <div className="text-center">
                <div className="text-2xl font-bold text-blue-600">{stats.activeJobPosts}</div>
                <div className="text-xs text-gray-500">Active Job Posts</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-green-600">{stats.shortlistedCandidates}</div>
                <div className="text-xs text-gray-500">Shortlisted Candidates</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-purple-600">{stats.totalCandidates}</div>
                <div className="text-xs text-gray-500">Total Candidates</div>
              </div>
            </div>
          </div>
          
          {/* Top Search Bar */}
          <div className="mt-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <Input
                placeholder="Search candidates by name, skills, or experience..."
                className="pl-10 h-12"
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              />
            </div>
          </div>
        </div>
        
        {/* Candidates List */}
        <div className="flex-1 p-6 overflow-y-auto">
          {loading ? (
            <div className="flex justify-center items-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            </div>
          ) : (
            <div className="grid gap-4">
              {candidates.map((candidate) => (
                <Card key={candidate.id} className="hover:shadow-md transition-shadow cursor-pointer">
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="flex items-start space-x-4">
                        <Avatar className="h-12 w-12">
                          <AvatarImage src={candidate.profileImage} />
                          <AvatarFallback className="bg-blue-100 text-blue-600 font-semibold">
                            {candidate.name.split(' ').map(n => n[0]).join('')}
                          </AvatarFallback>
                        </Avatar>
                        
                        <div className="flex-1">
                          <div className="flex items-center space-x-2 mb-2">
                            <h3 className="text-lg font-semibold text-gray-900">{candidate.name}</h3>
                            {candidate.availability === 'immediate' && (
                              <Badge className="bg-green-100 text-green-800">
                                <CheckCircle className="h-3 w-3 mr-1" />
                                Immediate Joining
                              </Badge>
                            )}
                          </div>
                          
                          <div className="flex items-center space-x-4 text-sm text-gray-600 mb-3">
                            <div className="flex items-center space-x-1">
                              <MapPin className="h-4 w-4" />
                              <span>{candidate.currentLocation}</span>
                            </div>
                            <div className="flex items-center space-x-1">
                              <Briefcase className="h-4 w-4" />
                              <span className="capitalize">{candidate.targetRole}</span>
                            </div>
                            <div className="flex items-center space-x-1">
                              <Clock className="h-4 w-4" />
                              <span>{candidate.experienceLevel}</span>
                            </div>
                          </div>
                          
                          <div className="flex flex-wrap gap-2 mb-3">
                            {candidate.keySkills.slice(0, 4).map((skill) => (
                              <Badge key={skill} variant="secondary" className="text-xs">
                                {skill}
                              </Badge>
                            ))}
                            {candidate.keySkills.length > 4 && (
                              <Badge variant="outline" className="text-xs">
                                +{candidate.keySkills.length - 4} more
                              </Badge>
                            )}
                          </div>
                          
                          <p className="text-sm text-gray-700 line-clamp-2">
                            {candidate.professionalSummary}
                          </p>
                        </div>
                      </div>
                      
                      <div className="flex flex-col space-y-2 ml-4">
                        <Button 
                          onClick={() => setSelectedCandidate(candidate)}
                          className="bg-blue-600 hover:bg-blue-700"
                        >
                          <Eye className="h-4 w-4 mr-2" />
                          View Profile
                        </Button>
                        <Button 
                          variant="outline"
                          onClick={() => handleShortlist(candidate.id)}
                        >
                          <Star className="h-4 w-4 mr-2" />
                          Shortlist
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </div>
      
      {/* Candidate Profile Detail Modal */}
      {selectedCandidate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-4xl max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-start mb-6">
              <div className="flex items-start space-x-4">
                <Avatar className="h-16 w-16">
                  <AvatarImage src={selectedCandidate.profileImage} />
                  <AvatarFallback className="bg-blue-100 text-blue-600 font-semibold text-lg">
                    {selectedCandidate.name.split(' ').map(n => n[0]).join('')}
                  </AvatarFallback>
                </Avatar>
                
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">{selectedCandidate.name}</h2>
                  <p className="text-gray-600">{selectedCandidate.currentLocation}</p>
                  <p className="text-blue-600 font-medium">{selectedCandidate.targetSalary}</p>
                </div>
              </div>
              
              <Button 
                variant="outline" 
                onClick={() => setSelectedCandidate(null)}
              >
                ×
              </Button>
            </div>
            
            {/* Professional Summary */}
            <div className="border border-gray-200 rounded-lg p-4 mb-6">
              <h3 className="font-semibold text-gray-900 mb-2">Professional Summary</h3>
              <p className="text-gray-700">{selectedCandidate.professionalSummary}</p>
            </div>
            
            {/* Skills */}
            <div className="mb-6">
              <h3 className="font-semibold text-gray-900 mb-3">Key Skills</h3>
              <div className="flex flex-wrap gap-2">
                {selectedCandidate.keySkills.map((skill) => (
                  <Badge key={skill} className="bg-blue-100 text-blue-800">
                    {skill}
                  </Badge>
                ))}
              </div>
            </div>
            
            {/* Contact Information */}
            <div className="mb-6">
              <h3 className="font-semibold text-gray-900 mb-3">Contact Information</h3>
              <div className="grid grid-cols-2 gap-4">
                <div className="flex items-center space-x-2">
                  <Phone className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-700">{selectedCandidate.phone}</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Mail className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-700">{selectedCandidate.email}</span>
                </div>
              </div>
            </div>
            
            {/* Action Buttons */}
            <div className="flex space-x-4 pt-4 border-t border-gray-200">
              <Button 
                onClick={() => handleShortlist(selectedCandidate.id)}
                className="flex-1 bg-green-600 hover:bg-green-700"
              >
                <Star className="h-4 w-4 mr-2" />
                Shortlist Candidate
              </Button>
              <Button 
                onClick={() => handleContact(selectedCandidate.id)}
                className="flex-1 bg-blue-600 hover:bg-blue-700"
              >
                <Phone className="h-4 w-4 mr-2" />
                Contact Candidate
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TalentSearchDashboard;